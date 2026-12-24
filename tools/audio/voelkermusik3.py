"""Kampfmusik der drei neuen Völker, gleicher Aufbau wie voelkermusik.py (5 Abschnitte × 3 Schichten, Anflug, Siegerritt).
Dunefang: Jagdtrommeln mit der Hand, 3-3-2, Geheul und Hyänenlachen, E phrygisch mit Tritonus
Bronzehorn: Kehlgesang, tiefe Hörner, Riesentrommeln, Tempelglocken, C dorisch und fünftönig, im Kampf Galopp
Tideshell: rauer Seemannschor im 6/8, Muschelhorn, Brandung, Strumstick, g-Moll
Alles ist in D notiert und wird beim Spielen versetzt (tr)."""
import voelkermusik as vm
from voelkermusik import *
from voelkermusik import _ch
import stimmen as st, stimmkunst as sk
NI = os.environ.get('NEUINST', os.path.expanduser('~/dl/neuinst')) + '/'
CH.update({'Ab/D': (2, [8, 0, 3]), 'Bb/D': (2, [10, 2, 5]), 'F5': (5, [5, 0, 5])})
SEAT.update({'conch': (-.22, .5, .55, .75), 'strum': (.3, .6, .28, .5), 'glass': (-.3, .7, .55, .35), 'nep': (.3, .8, .55, .5), 'giant': (0, .8, .3, .85), 'hand': (.12, .7, .28, .8), 'tom': (-.25, .7, .28, .6), 'log': (.4, .5, .3, .4), 'shake': (-.45, .5, .25, .3), 'sea': (0, 1, .1, .5), 'kehl': (0, .7, .32, .75), 'see': (0, 1, .36, .95), 'heul': (0, 1, .6, .5), 'lach': (0, 1, .4, .4), 'ruf': (0, 1, .3, .6)})
TR = {'dunefang': 2, 'bronzehorn': -2, 'tideshell': 5}
def extra3():
    p = sampler.C + 'extra3.pkl'
    if os.path.exists(p): sampler.I.update(pickle.load(open(p, 'rb'))); return
    X = {}; G = lambda d: sorted(f for f in glob.glob(NI + glob.escape(d) + '/*.wav'))
    def inst(name, files, sus, rx, dyn, form=lambda x: x, cut=9):
        X[name] = Inst(sus); off = []; L = []
        for f in files:
            b = os.path.basename(f)[:-4]; m = re.search(rx, b)
            if not m: continue
            x = hp(read(f), 25)[:n_(cut)]; x = x[onset(x):]; k = nm(m[1]); L.append((k, dyn(b), form(x)))
            if len(x) > n_(1.5) and len(off) < 14: off.append(f0_of(x) - k)
        o = 12 * round(np.median(off) / 12) if off else 12; print(name, len(L), 'Oktave', o, [int(v) for v in off])
        for k, d_, x in L:
            if sus and len(x) < n_(8.5):
                a, b = int(len(x) * .35), int(len(x) * .75); xf = n_(.15); y = x[:b].copy()
                if b - a < xf * 2: continue
                while len(y) < n_(9): seg = x[a - xf:b].copy(); w = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]; y[-xf:] = y[-xf:] * w[::-1] + seg[:xf] * w; y = np.concatenate([y, seg[xf:]])
                x = y[:n_(9)]
            X[name].add(k + o, d_, x, steady if sus else (lambda q: np.abs(q).max()))
    def muschel(x):
        """Muschelhorn: weicher Trichter, viel Atem, zwei Hohlraumtöne"""
        r = np.random.default_rng(len(x) % 991); e = follower(x.mean(1), .02, .1); n = np.stack([bp(r.standard_normal(len(x)), 350, 2200) for _ in (0, 1)], 1) * e[:, None]; y = lp(x, 850, 2); y = peak(peak(y, 420, 6, 1.4), 780, 3, 2.); return y / (np.abs(y).max() + 1e-9) + n / (np.abs(n).max() + 1e-9) * .07
    v = lambda b: {'v1': .3, 'v2': .6, 'v3': .9}.get(next((t for t in b.split('_') if t in ('v1', 'v2', 'v3')), ''), .7)
    inst('conch', [f for f in G('VSCO-2-CE/Brass/OldTrombone/Sustain') if '_v1_1' in f or '_v2_1' in f], True, r'_([A-G]#?\d)_', v, muschel)
    inst('strum', G('VCSL/Chordophones/Composite Chordophones/Strumstick/Finger'), False, r'_([A-G]#?\d)_', lambda b: {'vl1': .3, 'vl2': .6, 'vl3': .9}.get(b.split('_')[-2], .6), cut=4)
    inst('glass', G('VCSL/Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow'), True, r'_([A-G]#?\d)_', lambda b: .6)
    P = {}
    def perc(key, files, cut=5):
        P[key] = [norm(x[onset(x):][:n_(cut)]).astype(np.float32) for x in (read(f) for f in files)]
    D = 'VSCO-2-CE/VSCO 1 Percussion/drums/other/ethnic/giant/'
    for k, d in (('hand', 'hand'), ('mallet', 'mallet'), ('sticks', 'sticks')):
        F = G(D + d); perc(k + '_f', [f for f in F if '_hit_f' in f]); perc(k + '_m', [f for f in F if '_hit_m' in f or '_hit_p' in f] or [f for f in F if '_hit_f' in f])
    perc('tom', G('VCSL/Membranophones/Struck Membranophones/Tom 1/Mallet')); perc('log', G('VCSL/Idiophones/Struck Idiophones/Slit Drum')); perc('shake', G('VCSL/Idiophones/Struck Idiophones/Shaker, Large')); perc('sleigh', G('VCSL/Idiophones/Struck Idiophones/Sleigh Bells')); perc('ocean', G('VCSL/Membranophones/Other Membranophones/Ocean Drum'), 20)
    N = [read(f) for f in G('VCSL/Idiophones/Struck Idiophones/Hand Bells, Nepalese')]; P['nep'] = []
    for x in N:
        x = x[onset(x):][:n_(8)]; y = x.mean(1)[:SR * 3]; F = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 18)); f = np.arange(len(F)) * SR / (1 << 18); w = f > 150; g = f[w][F[w].argmax()]; print('Glocke', round(g, 1)); P['nep'].append((g, norm(x).astype(np.float32)))
    X['p3'] = P; pickle.dump(X, open(p, 'wb')); sampler.I.update(X)
P3 = lambda k: sampler.I['p3'][k]
def hit(s, kind, beat, pat, dyn=.7, r=1., g=1., seat=None, art=None):
    """pat: [(Schlag, Akzent)...] in Schlägen"""
    for i, (q, a) in enumerate(pat):
        d = np.clip(dyn * a + s.r.normal(0, .04), .08, 1); key = kind if kind + '_f' not in sampler.I['p3'] else kind + ('_f' if d > .5 else '_m'); L = P3(key); x = L[(i * 7 + int(beat) * 3) % len(L)].astype(float); x = rs(x, r * s.r.uniform(.985, 1.015)); x = shelf(x, 2500, -8 + 9 * d)
        if art: x = fade(x[:n_(art)], .0005, art * .6)
        s.put(seat or {'hand': 'hand', 'mallet': 'giant', 'sticks': 'giant'}.get(kind, kind if kind in SEAT else 'shake'), x * db(-22 * (1 - d)), s.t(beat + q) + s.r.normal(0, .005), g)
def nep(s, midi, beat, g=1., v=0):
    f, x = P3('nep')[v % 3]; t = 440 * 2 ** ((midi + s.tr - 69) / 12); q = t / f
    while q > 1.5: q /= 2
    while q < .4: q *= 2
    s.put('nep', fade(rs(x.astype(float), q), .0005, 1.5), s.t(beat), g)
_L = {}
def quelle(i, a=0., b=2.5):
    if (i, a) not in _L: _L[i, a] = sk.laut(read(st.find('gesang', f'chant{i}')).mean(1), a, b)
    return _L[i, a]
st.SRC.update({'gesang': ('creepy-incoherent-chanting', None), 'brandung': ('beach-ocean-waves', 'jasinski')})
def kehle(s, beat, dur, ob=((0, 8), (1, 8)), midi=38, g=1., pf=.5, saat=0, q=3):
    d = s.t(beat + dur) - s.t(beat); x = sk.kehlgesang(quelle(q), 440 * 2 ** ((midi + s.tr - 69) / 12), d, ob, .86, saat, pf); n = len(x); x *= np.interp(np.linspace(0, d, n), [0, .25, d - .35, d], [0, 1, .9, 0]); s.put('kehl', pan(x, (-1) ** saat * .15), s.t(beat), g); s.log.append((s.t(beat), s.t(beat + dur), midi + 12 + s.tr, .3))
def silben(wer, f, form, lauf, saat):
    """je Silbe ein anderer Laut aus den Aufnahmen, weich überblendet: so klingt die Zeile nach Worten statt nach einem Dauerton"""
    K = sorted(set(wer[wer > 0])) or [3]; g = np.hanning(17); g /= g.sum(); y = 0; W = {k: np.convolve(wer == k, g, 'same') for k in K}; W[K[0]] = W[K[0]] + (wer == 0); H = sum(W.values()) + 1e-9
    for k in K: q = sk.singe(quelle(k), f, form, .05, lauf, saat); q = q / (np.sqrt((q ** 2).mean()) + 1e-9); y = y + q * np.interp(np.arange(len(q)) / SR, np.arange(len(f)) / 200, W[k] / H)
    return y
def rotte(s, beat, notes, dyn=.8, n=10, okt=(-12, -12, 0), g=1., stoss=.35, form=1., rauh=.16, seat='see', quellen=(12, 3, 9, 4), lauf=(.5, .9)):
    """Männerchor aus echten Stimmaufnahmen: jeder Sänger singt die ganze Zeile, zieht von unten in die Töne und setzt jede Silbe neu an"""
    T = s.t(beat); end = s.t(beat + sum(d for _, d, *_ in notes)); L = end - T; m = int(L * 200) + 40; key = ('rotte', s.bpm, s.tr, tuple(notes), n, okt, form, rauh, beat, quellen, lauf)
    if key not in _ch:
        o = np.zeros((n_(L + .6), 2)); tt = np.arange(m) / 200
        for i in range(n):
            r = np.random.default_rng(i * 31 + 7); late = r.uniform(-.012, .045); f = np.zeros(m); a = np.zeros(m); wer = np.zeros(m, int); b = beat; p = None; silbe = 0
            for midi, d, *_ in notes:
                t0, t1 = s.t(b) - T + late + r.normal(0, .008), s.t(b + d) - T + late; b += d
                if midi is None: p = None; continue
                w = (tt >= t0) & (tt < t1); u = tt[w] - t0; wer[tt >= t0] = quellen[(silbe * 2 + silbe // 3) % len(quellen)]; silbe += 1; hz = midi + s.tr + okt[i % len(okt)] + r.normal(0, .12); zug = (-1.6 if p is None else np.clip((p - hz) * .8, -3, 3)) * np.exp(-u / .045); vib = .16 * np.sin(2 * np.pi * r.uniform(4.6, 5.6) * u + r.uniform(0, 6)) * np.clip((u - .35) / .4, 0, 1)
                f[w] = 440 * 2 ** ((hz + zug + vib - 69) / 12); a[w] = np.minimum(np.clip(u / .035, 0, 1), np.clip((t1 - t0 - u) / .07, 0, 1)) * ((1 - stoss) + stoss * np.exp(-u / .22)); p = hz
            f = np.where(f > 0, f, 110.); f *= sk.zittern(m, 9, 3, r); y = silben(wer, f, form * r.uniform(.94, 1.07), r.uniform(*lauf), i); y = y / (np.sqrt((y ** 2).mean()) + 1e-9)
            e = np.interp(np.arange(len(y)) / SR, tt, a); w = lp(r.standard_normal(len(y)), 14); w /= w.std() + 1e-9; y = y * e * (1 - rauh * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(r.uniform(38, 60) * (1 + .25 * w)) / SR))) + bp(r.standard_normal(len(y)), 900, 4000) * e * .05; y = y[:len(o)]; o[:len(y)] += pan(y, r.uniform(-.85, .85))
        o = shelf(peak(hp(o, 70), 2600, 2, .8), 180, 2, False); _ch[key] = o / n ** .5 * .16
    s.put(seat, _ch[key] * db(-20 * (1 - dyn)), T, g); b = beat
    for midi, d, *_ in notes:
        if midi is not None: s.log.append((s.t(b), s.t(b + d), midi + s.tr, dyn * .7))
        b += d
def heul(s, beat, midi, dauer, g=1., k=16, p=0., fern=True):
    x = sk.geheul(quelle(k), 440 * 2 ** ((midi + s.tr - 69) / 12), dauer, .8, k + int(midi)); s.put('heul', pan(lp(x, 3200) if fern else x, p), s.t(beat), g)
def meute(s, beat, midi=69, dauer=3., g=1., n=4):
    for i in range(n): heul(s, beat + i * .55, midi + (0, 3, -2, 7)[i], dauer * (1, .8, .9, .7)[i], g * (.9, .6, .6, .45)[i], (16, 23)[i % 2], (-.5, .6, .1, -.8)[i])
def ruf(s, beat, namen, g=1., n=6, r=(.85, 1.05), L=1., seat='ruf', saat=0):
    """Rufe der Rotte aus den eigenen Stimmdateien (stimmen3.py)"""
    key = ('ruf', tuple(namen), n, r, L, saat)
    if key not in _ch:
        q = np.random.default_rng(saat + 3); o = np.zeros((n_(L + .4), 2)); V = dsp.__file__.replace('tools/audio/dsp.py', 'game/assets/audio/voice/')
        for i in range(n): x = read(V + namen[i % len(namen)] + '.mp3').mean(1); x = rs(x[onset(x[:, None]):], q.uniform(*r))[:n_(L)]; x = fade(norm(x), .004, L * .3); a = n_(q.uniform(0, .05)); y = pan(x, q.uniform(-.9, .9)); o[a:a + len(y)] += y[:len(o) - a]
        _ch[key] = norm(hp(o, 100))
    s.put(seat, _ch[key], s.t(beat), g)
def see(s, a, b, g=1., r=.6, v=0):
    """Brandung unter dem ganzen Abschnitt: vier Wellenaufnahmen, langsamer gespielt, in ruhiger Folge übereinander"""
    q = np.random.default_rng(v + 40); W4 = [rs(read(st.find('brandung', f'wave_0{i}_cc0-18363__jasinski__alkaibeach')), r * k) for i, k in ((1, 1.), (2, .8), (3, .8), (4, 1.))]; at, end, i = s.t(a), s.t(b), v
    while at < end:
        x = W4[i % 4]; x = x if x.ndim == 2 else np.stack([x, x], 1); s.put('sea', pan(fade(norm(hp(x, 60)), min(1.4, len(x) / SR * .4), min(2., len(x) / SR * .5)), q.uniform(-.6, .6)), at, g * q.uniform(.7, 1)); at += len(x) / SR * q.uniform(.45, .6); i += 1
def summe(M, n):
    assert abs(sum(q[1] for q in M) - n) < 1e-6, (sum(q[1] for q in M), n); return M
hoch = lambda M, k: [(None if a is None else a + k, *r) for a, *r in M]
# ================================================= DUNEFANG 132/min, D notiert, klingt in E
o_ = 1.5
DU = [(['D5', 'D5', 'Eb/D', 'D5', 'D5', 'C/D', 'Eb/D', 'D5'], [(50, o_), (53, o_), (51, 1), (50, 3), (None, 1), (51, o_), (56, o_), (55, 1), (50, 3), (None, 1), (57, o_), (56, o_), (53, 1), (51, o_), (48, o_), (51, 1), (55, o_), (53, o_), (51, 1), (50, 4)]),
      (['D5', 'D5', 'D5', 'Eb/D', 'Gm/D', 'Gm/D', 'Eb/D', 'D5'], [(62, .5), (62, .5), (63, .5), (62, .5), (60, 1), (57, 1), (62, 1), (65, 1), (63, 2), (62, .5), (62, .5), (63, .5), (62, .5), (60, 1), (57, 1), (63, 1), (62, 1), (58, 2), (67, o_), (65, .5), (62, 1), (58, 1), (67, 1), (68, 1), (70, 2), (67, o_), (65, o_), (63, 1), (62, 4)]),
      (['D5'] * 8, [(None, 6), (50, o_), (51, .5), (None, 6), (56, o_), (50, .5), (None, 6), (50, o_), (51, .5), (None, 4), (56, 1), (53, 1), (51, 1), (50, 1)]),
      (['D5', 'D5', 'Bb/D', 'Bb/D', 'Gm/D', 'Gm/D', 'Eb/D', 'D5'], [(69, 3), (70, 1), (69, 4), (65, 3), (67, 1), (65, 4), (62, 3), (63, 1), (67, 2), (65, 2), (63, 3), (62, 1), (62, 4)]),
      (['D5', 'D5', 'Eb', 'Eb', 'F', 'F', 'Ab/D', 'A'], [(50, o_), (57, o_), (58, 1), (57, o_), (53, o_), (50, 1), (51, o_), (58, o_), (60, 1), (58, o_), (55, o_), (51, 1), (53, o_), (60, o_), (62, 1), (60, o_), (57, o_), (53, 1), (56, 1), (60, 1), (63, 1), (68, 1), (69, o_), (64, o_), (61, 1)])]
for _, m in DU: summe(m, 32)
J1 = [(0, 1), (.75, .45), (o_, .9), (2.25, .4), (3, .95), (3.5, .55)]; J2 = [(0, 1), (.5, .4), (.75, .5), (o_, .9), (2, .4), (2.25, .5), (2.5, .45), (3, .95), (3.25, .5), (3.5, .7), (3.75, .55)]
def dune(sec, lay):
    s = Score(132, 8, loop=False, tail=3, sd=500 + sec * 3 + lay, transpose=2); H, M = DU[sec]; P = bars(H); q = sec == 3; tr = sec == 2
    if lay == 0:
        didge(s, 0, 16, sec % 3, .8); didge(s, 16, 16, 3 + sec % 3, .8)
        for b in range(0, 32, 4):
            hit(s, 'hand', b, J1 if not q else [(0, .9), (o_, .6), (3, .7)], .62, .8, 1.); fr(s, b, [(k / 2, .85 if k in (0, 3, 6) else .4) for k in range(8)] if not q else [(0, .7), (3, .5)], .45, False, .8); hit(s, 'shake', b, [(k / 2 + .5, .7 if k % 2 else .45) for k in range(7)], .5, 1., .7, art=.2)
            if not q: hit(s, 'log', b, [(o_, .8), (2.5, .5), (3.5, .7)] if b % 8 else [(.75, .5), (3, .8)], .55, .9, .8)
        arp(s, P, 'psalteryPl', [0, None, None, 2, None, 1, None, None] if not q else [3, None, None, 4, None, None, 2, None], .5, 50, .6, (1, .6, .8), g=1.1, rel=.8)
        if q: s.line('psaltery', 0, M, .5, g=.9); meute(s, 2, 69, 3.4, .5, 2); heul(s, 18, 65, 3., .45, 23, .6)
        elif tr: ruf(s, 7, ['ack_dunefang_2', 'ack_dunefang_4'], .35, 3, (.9, 1.1), 1., 'lach'); ruf(s, 23, ['ack_dunefang_2'], .3, 2, (.8, .95), 1., 'lach', 1); heul(s, 12, 69, 3., .5)
        else: s.line('bassoon', 0, M if min(a or 99 for a, *_ in M) < 57 else hoch(M, -12), .5, g=1.); s.line('strum', 0, M if min(a or 99 for a, *_ in M) < 57 else hoch(M, -12), .6, g=.9, rel=.6); heul(s, 29, 69, 2.6, .28, 23, -.5)
    if lay == 1:
        arp(s, P, 'spic', [0, 0, 0, 1, 0, 0, 2, 0], .5, 38, .72, (1, .5, .6, .9, .5, .5, .9, .6), rel=.1, art=.7, g=1.1); arp(s, P, 'strum', [2, None, 3, 2, None, 3, 4, None], .5, 50, .75, g=.9, rel=.4)
        if tr: s.line('trombone', 0, M, .85, layers=2, legato=False, art=.8); s.line('tuba', 0, hoch(M, -12), .8, g=.8, legato=False, art=.8)
        else: m = M if min(a or 99 for a, *_ in M) < 57 else hoch(M, -12); s.line('celli', 0, m, .85, layers=3, g=1.1, legato=q); s.line('horn', 0, m, .75, layers=2, g=.8, legato=q, art=.9)
        for b in range(0, 32, 4):
            f = b % 16 == 12; hit(s, 'mallet', b, [(0, 1), (o_, .85), (3, .95)], .85, .85, 1.); hit(s, 'hand', b, J2, .8, .9, 1.); hit(s, 'tom', b, [(k / 4, 1 if k % 3 == 0 else .55) for k in range(8, 16)] if f else [(.75, .6), (2.25, .7), (3.5, .8)], .75, .8, 1.); fr(s, b, [(k / 4, 1 if k in (0, 6, 12) else .4) for k in range(16)], .6, False, .8); hit(s, 'log', b, [(o_, 1), (2.5, .7), (3.5, .9)], .7, 1., .9)
            if b % 8 == 4: ruf(s, b + 3, ['attack_dunefang_2', 'attack_dunefang_8', 'hurt_dunefang_1'], .34, 5, (.8, 1.), .5)
        if sec in (1, 2, 4): ruf(s, 14.5, ['ack_dunefang_2', 'attack_dunefang_4', 'ack_dunefang_4'], .3, 4, (.85, 1.1), 1.1, 'lach', 2)
        meute(s, 0, 69, 2.6, .3, 3)
    if lay == 2:
        V = {'D5': (62, 69, 74), 'Eb/D': (63, 67, 70), 'C/D': (60, 64, 67), 'Gm/D': (62, 67, 70), 'Bb/D': (62, 65, 70), 'Eb': (63, 67, 70), 'F': (65, 69, 72), 'Ab/D': (60, 63, 68), 'A': (61, 64, 69)}
        for c, b, d in P:
            for h, L in ((0, .5), (o_, .5), (3, .7)): [s.play('trombone', m - 12, b + h, L, .9, rel=.12, g=.6) for m in V[c]]; [s.play('trumpet', m, b + h, L * .7, .8, rel=.12, g=.45) for m in V[c][:2]]
        hi = M if min(a or 99 for a, *_ in M) >= 57 else hoch(M, 12); s.line('violins', 0, hoch(hi, 12) if max(a or 0 for a, *_ in hi) < 71 else hi, .85, layers=3, g=.9, legato=q); arp(s, P, 'spic', [4, 3, 2, 5, 3, 2, 4, 3], .25, 50, .65, (1, .5, .6, .9, .5, .6), rel=.1, art=.75, seat='spicV')
        for b in range(0, 32, 4): hit(s, 'mallet', b, [(0, 1), (3, .9)], 1., .72, 1.1); hit(s, 'sticks', b, [(k / 4, 1 if k in (0, 6, 12) else .5) for k in range(16)], .7, 1.1, .7); hit(s, 'tom', b, [(k / 2, 1 if k in (0, 3, 6) else .6) for k in range(8)], .8, 1.1, .8)
        meute(s, 0, 74, 2.8, .5, 4); meute(s, 16, 72, 2.8, .5, 4); ruf(s, 8, ['attack_dunefang_4', 'ack_dunefang_4', 'ack_dunefang_2'], .4, 6, (.9, 1.2), 1.2, 'lach', 5); ruf(s, 24, ['attack_dunefang_2', 'attack_dunefang_8', 'hurt_dunefang_3'], .45, 8, (.8, 1.05), .6, saat=6); cym(s, 'cymbal_crash2', 0, .45); troll(s, 38, 28, 4, -14, 0)
    return s
# ================================================= BRONZEHORN 84/min, D notiert, klingt in C
BR = [(['Dm', 'Dm', 'C', 'C', 'F', 'G', 'Dm', 'Dm'], [(50, 3), (53, 1), (57, 4), (55, 2), (53, 1), (52, 1), (48, 4), (53, 2), (57, 2), (59, 1), (55, 1), (62, 2), (57, 3), (55, 1), (50, 4)]),
      (['Dm', 'F', 'C', 'G', 'Dm', 'F', 'G', 'Dm'], [(62, o_), (60, .5), (57, 2), (60, 1), (62, 1), (65, 2), (64, o_), (62, .5), (60, 2), (59, 1), (62, 1), (67, 2), (69, o_), (67, .5), (65, 2), (65, 1), (67, 1), (69, 2), (67, 1), (65, 1), (62, 1), (59, 1), (62, 4)]),
      (['Dm', 'Dm', 'C', 'C', 'F', 'F', 'G', 'Dm'], [(62, .5), (62, .25), (62, .25), (65, 1), (67, 1), (65, 1), (62, 2), (57, 2), (60, .5), (60, .25), (60, .25), (64, 1), (67, 1), (64, 1), (60, 2), (55, 2), (65, .5), (65, .25), (65, .25), (69, 1), (72, 1), (69, 1), (65, 2), (60, 2), (67, 1), (71, 1), (74, 1), (71, 1), (69, 2), (62, 2)]),
      (['Dm', 'Dm', 'Am', 'Am', 'F', 'C', 'G', 'Dm'], [(69, 3), (67, 1), (69, 4), (64, 3), (62, 1), (64, 4), (65, 2), (69, 2), (67, 3), (64, 1), (62, 2), (59, 2), (62, 4)]),
      (['Dm', 'C', 'Bb', 'C', 'Dm', 'F', 'G', 'A'], [(62, 2), (69, 2), (67, 2), (64, 2), (65, 2), (70, 2), (72, 2), (67, 2), (74, 2), (69, 2), (72, 2), (69, 1), (65, 1), (71, 2), (74, 2), (73, 2), (76, 2)])]
for _, m in BR: summe(m, 32)
GAL = [(k + a, d) for k in range(4) for a, d in ((0, 1 if k % 2 == 0 else .85), (.5, .5), (.75, .6))]
OB = (((0, 8), (.2, 8), (.25, 9), (.45, 9), (.5, 12), (.7, 12), (.75, 9), (1, 8)), ((0, 6), (.2, 6), (.25, 8), (.5, 9), (.6, 9), (.65, 8), (1, 6)), ((0, 8), (.1, 9), (.2, 12), (.3, 9), (.4, 8), (.6, 6), (.8, 8), (1, 8)))
def bronze(sec, lay):
    s = Score(84, 8, loop=False, tail=3, sd=600 + sec * 3 + lay, transpose=-2, rubato=.02); H, M = BR[sec]; P = bars(H); q = sec == 3; tief = min(a for a, *_ in M) < 55; m = M if tief else hoch(M, -12)
    if lay == 0:
        kehle(s, 0, 15.5, OB[sec % 3], 38, .75 if q else .55, .9 if q else .5, sec); kehle(s, 16, 15.5, OB[(sec + 1) % 3], 38, .75 if q else .55, .9 if q else .5, sec + 1, 4)
        if q: s.line('recorderLow', 0, hoch(M, 0), .5, g=1.)
        else: s.line('horn', 0, m, .42, layers=2, g=1.15)
        pad(s, P, ['celli', 'violas', 'violas'], 55, .3, g=.7); low(s, P, .36, (('basses', 36, 2),)); arp(s, P, 'folkharp', [0, None, 2, 3, None, 2, 4, None], .5, 45, .45, g=.8, rel=1.)
        for i, (b, k) in enumerate(((0, 74), (6, 69), (12, 72), (16, 74), (22, 67), (28, 69))): nep(s, k, b, .45 if q else .32, i)
        for b in range(0, 32, 4): hit(s, 'mallet', b, [(0, .9), (2.5, .4)] if b % 8 else [(0, 1), (3, .5)], .55 if not q else .4, .72, 1.); hit(s, 'sleigh', b, [(1, .6), (3, .7)], .4, .8, .35)
        s.line('glass', 0, [(69, 8), (67, 8), (72, 8), (69, 8)], .4, g=.7); gong(s, 0, 'gong_p', .35, .6)
    if lay == 1:
        s.line('horn', 0, m, .85, layers=3, g=1.2); s.line('trombone', 0, m, .65, layers=2, g=.7); low(s, P, .7, (('basses', 36, 2), ('tuba', 34, 1))); pad(s, P, ['celli', 'violas', 'violas'], 57, .5, g=.7); arp(s, P, 'spic', [0, 0, 0, 0, 2, 2, 0, 0], .25, 38, .66, (1, .1, .6, .7), rel=.1, art=.75, g=1.1)
        for b in range(0, 32, 4):
            f = b % 16 == 12; hit(s, 'mallet', b, [(0, 1), (2, .85)] + ([(3, .8), (3.5, .9)] if f else []), .9, .72, 1.1); hit(s, 'hand', b, GAL, .75, .85, .9); drums(s, b, [(0, 1), (6, .6), (8, .85), (14, .6)], -4, .8, .8); timp(s, [(38, b, .7), (45, b + 3, .5)])
            rotte(s, b, [(38, .8), (None, 1.2), (38, .8), (None, 1.2)], .75, 8, (0, 12, 0), .8, .6, .82, .3, 'ruf')
        nep(s, 74, 0, .4); nep(s, 69, 16, .4, 1); gong(s, 0, 'gong_mf', .5, .6); kehle(s, 0, 31, OB[sec % 3], 38, .5, .4, sec)
    if lay == 2:
        ho = hoch(M, 12) if tief else M; s.line('trumpet', 0, ho if max(a for a, *_ in ho) <= 79 else hoch(ho, -12), .8, layers=3, det=4, g=.8); s.line('violins', 0, ho if max(a for a, *_ in ho) > 74 else hoch(ho, 12), .85, layers=3, g=.9); rotte(s, 0, m, .95, 14, (0, -12, -12), 1.25, .3, .94, .18)
        arp(s, P, 'spic', [4, 3, 4, 5, 4, 3, 4, 5], .25, 50, .65, (1, .5, .7, .6), rel=.1, art=.75, seat='spicV')
        for c, b, d in P: [s.play('trombone', bass(c, 45) + k, b + h, L, .92, rel=.15, g=.6) for k in (0, 7) for h, L in ((0, 1.4), (o_, .4), (2, 1.8)) if h < d]
        for b in range(0, 32, 4): hit(s, 'mallet', b, [(0, 1), (o_, .8), (2, 1), (3.5, .8)], 1., .62, 1.1); hit(s, 'sticks', b, GAL, .8, .9, .8); s.put('anvil', anvil(.6, b % 3), s.t(b + 2), .35)
        gong(s, 0, 'gong_f', .55, .6); gong(s, 16, 'gong_mf', .5, .6); cym(s, 'cymbal_crash2', 0, .5); troll(s, 38, 28, 4, -14, 0); nep(s, 74, 0, .5); nep(s, 74, 16, .5, 1)
    return s
# ================================================= TIDESHELL 6/8, Achtel = 168, D notiert, klingt in G
TI = [(['Dm', 'Dm', 'C', 'Dm', 'F', 'C', 'A', 'Dm'], [(62, 2), (62, 1), (65, 2), (62, 1), (69, 3), (65, 3), (67, 2), (67, 1), (64, 2), (60, 1), (62, 6), (69, 2), (69, 1), (72, 2), (69, 1), (67, 3), (64, 3), (64, 2), (64, 1), (61, 2), (64, 1), (62, 6)]),
      (['Dm', 'C', 'Bb', 'F', 'Gm', 'Dm', 'A', 'Dm'], [(62, 1), (64, 1), (65, 1), (69, 3), (67, 2), (65, 1), (64, 3), (65, 1), (67, 1), (69, 1), (70, 3), (69, 2), (67, 1), (65, 3), (70, 2), (69, 1), (67, 2), (70, 1), (69, 2), (65, 1), (62, 3), (64, 2), (65, 1), (64, 2), (61, 1), (62, 6)]),
      (['Dm', 'Dm', 'Eb', 'Eb', 'Dm', 'Dm', 'Bb', 'A'], [(62, 1), (62, 1), (62, 1), (65, 3), (69, 3), (65, 3), (63, 1), (63, 1), (63, 1), (67, 3), (70, 3), (67, 3), (62, 1), (62, 1), (62, 1), (65, 3), (69, 3), (65, 3), (70, 3), (65, 3), (69, 3), (61, 3)]),
      (['Dm', 'Dm', 'F', 'F', 'C', 'C', 'Gm', 'Dm'], [(69, 6), (62, 3), (65, 3), (72, 6), (69, 6), (67, 6), (64, 3), (60, 3), (62, 3), (67, 3), (62, 6)]),
      (['Bb', 'C', 'Dm', 'Dm', 'Gm', 'C', 'A', 'Dm'], [(70, 3), (74, 3), (72, 3), (67, 3), (69, 3), (65, 3), (62, 6), (70, 3), (67, 3), (72, 3), (76, 3), (73, 3), (69, 3), (74, 6)])]
for _, m in TI: summe(m, 48)
HAU = ['attack_tideshell_6', 'attack_tideshell_7', 'attack_tideshell_8', 'hurt_tideshell_1', 'hurt_tideshell_4']
def tide(sec, lay):
    s = Score(168, 8, loop=False, tail=3, sd=700 + sec * 3 + lay, transpose=5, bpb=6, rubato=.03); H, M = TI[sec]; P = [(c, i * 6, 6) for i, c in enumerate(H)]; q = sec == 3; sturm = sec == 2; m = hoch(M, -12)
    if lay == 0:
        see(s, 0, 48, .55 if q else .4, .6, sec); 
        if q: s.line('conch', 0, m, .5, g=1.2, layers=2, det=9); s.line('oboe', 24, [(67, 6), (64, 3), (60, 3), (62, 3), (67, 3), (62, 6)], .4, g=.7)
        elif sturm: s.line('conch', 0, [(50, 11), (None, 1), (51, 11), (None, 1), (50, 11), (None, 1), (46, 6), (45, 6)], .6, g=1.2, layers=2, det=12); s.line('celli', 0, m, .45, layers=2, g=.9)
        else: s.line({0: 'violas', 1: 'clarinet', 4: 'horn'}[sec], 0, m, .5, layers=2, g=1.1); rotte(s, 24, m[next(i for i in range(len(m)) if sum(x[1] for x in m[:i]) == 24):], .6, 7, (-12, -12, 0), .9, .3)
        arp(s, P, 'strum', [0, None, 2, 3, None, 2], 1, 45, .6, (1, .6, .7), g=1., rel=.7); pad(s, P, ['violas', 'celli', 'violas'], 57, .3, g=.65); low(s, P, .38, (('basses', 24, 2),))
        for b in range(0, 48, 6): hit(s, 'mallet', b, [(0, .9), (3, .55)], .5 if not q else .35, .8, 1.); fr(s, b, [(0, .8), (2, .4), (3, .7), (5, .45)], .42, True, .7); hit(s, 'log', b, [(3, .6), (5, .4)], .4, .7, .6)
    if lay == 1:
        rotte(s, 0, m, .92, 14, (-12, -12, 0), 1.3, .4, 1., .18); s.line('horn', 0, m, .7, layers=2, g=.75); s.line('celli', 0, m, .75, layers=2, g=.7); low(s, P, .68, (('basses', 24, 2), ('tuba', 28, 1))); arp(s, P, 'spic', [0, 0, 2, 3, 0, 2], 1, 38, .7, (1, .55, .65, .9, .55, .65), rel=.12, art=.7, g=1.1); arp(s, P, 'strum', [0, 2, 3, 4, 3, 2], 1, 45, .75, (1, .6, .7), g=.8, rel=.4)
        for b in range(0, 48, 6):
            f = b % 24 == 18; hit(s, 'mallet', b, [(0, 1), (3, .85)] + ([(4, .7), (5, .85)] if f else []), .9, .75, 1.1); drums(s, b, [(0, 1), (8, .5), (12, .85), (20, .6)], -4, .8, .8); hit(s, 'tom', b, [(2, .6), (3, .9), (5, .7)], .7, .75, .8); fr(s, b, [(k, 1 if k % 3 == 0 else .5) for k in range(6)], .6, True, .7); ruf(s, b + 3, HAU, .28, 6, (.8, .95), .45, saat=b % 12)
        s.line('conch', 0, [(38, 12), (None, 12), (38, 12)], .8, g=.9, layers=2, det=12); see(s, 0, 48, .25, .55, sec); cym(s, 'cymbal_crash1', 0, .4)
    if lay == 2:
        rotte(s, 0, m, 1., 16, (0, -12, -12, 0), 1.25, .3, 1., .2); s.line('trumpet', 0, M if max(a for a, *_ in M) <= 72 else m, .8, layers=3, det=4, g=.75); s.line('violins', 0, hoch(M, 12) if max(a for a, *_ in M) <= 72 else M, .85, layers=3, g=.85); arp(s, P, 'spic', [4, 3, 4, 5, 4, 3, 5, 4, 5, 6, 5, 4], .5, 45, .66, (1, .5, .6, .8, .5, .6), rel=.1, art=.75, seat='spicV')
        for c, b, d in P: [s.play('trombone', bass(c, 40) + k, b + h, L, .92, rel=.15, g=.6) for k in (0, 7, 12) for h, L in ((0, 2.6), (3, 1.7), (5, .8))]
        for b in range(0, 48, 6): hit(s, 'mallet', b, [(0, 1), (3, .95), (5, .8)], 1., .65, 1.1); hit(s, 'sticks', b, [(k / 2, 1 if k % 6 == 0 else .5) for k in range(12)], .7, .9, .7)
        for b in (0, 24): cym(s, 'cymbal_crash2', b, .5); s.put('sea', fade(P3('ocean')[b % 3].astype(float), .3, 2), s.t(b), .8)
        gong(s, 0, 'gong_mf', .4, .55); troll(s, 33, 42, 6, -14, 0)
    return s
# ================================================= Anflug und Siegerritt
def intro3(v):
    if v == 'dunefang':
        s = Score(132, 4, loop=False, tail=4, sd=21, transpose=2); b0 = 9.46; P = [('D5', 0, 4), ('Eb/D', 4, 5.46), ('D5', b0, 6)]; didge(s, 0, 14, 1, 1.); meute(s, 0, 69, 3.2, .8, 4); [hit(s, 'hand', b, J1, .45 + .05 * b, .8) for b in (0, 4)]; hit(s, 'tom', 8, [(k / 4, .5 + .08 * k) for k in range(6)], .8, .8); mm = [(50, o_), (57, o_), (56, 1), (50, 3)]; s.line('trombone', b0, mm, 1., layers=2); s.line('horn', b0, mm, 1., layers=3); [hit(s, 'mallet', b0 + k, [(0, 1), (o_, .9), (3, 1)], 1., .72, 1.1) for k in (0, 4)]; ruf(s, b0 + 4, ['ack_dunefang_2', 'attack_dunefang_4', 'ack_dunefang_4'], .6, 5, (.85, 1.1), 1.3, 'lach', 4)
    if v == 'bronzehorn':
        s = Score(84, 4, loop=False, tail=5, sd=22, transpose=-2); b0 = 6.02; P = [('Dm', 0, 3), ('C', 3, 3.02), ('Dm', b0, 5)]; kehle(s, 0, 11, OB[0], 38, 1., .8); nep(s, 74, 0, .7); nep(s, 69, 3, .6, 1); nep(s, 74, b0, .8); hit(s, 'mallet', 0, [(0, .8), (3, .7), (5, .6), (5.5, .8)], .8, .72); mm = [(50, 1), (57, 1), (62, 3)]; s.line('horn', 0, [(38, 3), (43, 3.02)], .7, layers=3, g=1.2); s.line('horn', b0, mm, 1., layers=3, g=1.2); s.line('trombone', b0, mm, .9, layers=2); rotte(s, b0, [(50, 5)], .95, 14, (0, -12, 0), 1.3, .2, .94, .18); gong(s, b0, 'gong_f', .7, .6); hit(s, 'mallet', b0, [(0, 1), (1, .8), (2, 1)], 1., .66, 1.1)
    if v == 'tideshell':
        s = Score(168, 4, loop=False, tail=5, sd=23, transpose=5, bpb=6); b0 = 12.04; P = [('Bb', 0, 6), ('C', 6, 6.04), ('Dm', b0, 9)]; see(s, 0, 24, 1., .6); s.line('conch', 0, [(38, 5), (None, 1), (45, 5.5)], .9, g=1.5, layers=2, det=10); mm = [(50, 1), (53, 1), (57, 1), (62, 6)]; rotte(s, b0, mm, 1., 16, (0, -12, -12), 1.45, .3, 1., .2); s.line('horn', b0, mm, .95, layers=3); s.line('trombone', b0, mm, .85, layers=2, g=.8); hit(s, 'mallet', b0, [(0, 1), (3, 1), (6, .9)], 1., .7, 1.1); hit(s, 'mallet', 0, [(0, .7), (6, .8), (9, .7), (10.5, .8)], .8, .7); s.put('sea', fade(P3('ocean')[0].astype(float), .3, 2), s.t(b0), 1.)
    pad(s, P[:-1], ['violas', 'celli', 'violas'], 58, .4, g=.8); low(s, P, .6, (('basses', 36 if v != 'tideshell' else 24, 2), ('tuba', 34 if v != 'tideshell' else 28, 1))); troll(s, 38, b0 - 2.5, 2.5, -18, -1); cym(s, 'cymbal_swell1', b0, .5, True); cym(s, 'cymbal_crash1', b0, .5); return s
def sieg3(v):
    H, M, bpm, L = {'dunefang': (['D5', 'D5', 'Bb/D', 'C/D', 'Gm/D', 'Gm/D', 'C/D', 'D'], [(62, o_), (62, .5), (65, 1), (62, 1), (69, 2), (67, 1), (65, 1), (65, o_), (62, .5), (58, 1), (62, 1), (64, 2), (60, 2), (67, o_), (65, .5), (62, 1), (58, 1), (67, 1), (69, 1), (70, 2), (67, o_), (64, o_), (60, 1), (62, 4)], 124, 4),
        'bronzehorn': (['Dm', 'C', 'Bb', 'F', 'Gm', 'Dm', 'G', 'D'], [(62, 2), (69, 2), (67, 2), (64, 1), (60, 1), (65, 2), (70, 2), (69, 3), (65, 1), (70, 2), (67, 1), (62, 1), (69, 2), (65, 1), (62, 1), (67, 2), (71, 2), (74, 4)], 80, 4), 'tideshell': (TI[0][0][:-1] + ['D'], TI[0][1], 160, 6)}[v]
    summe(M, 8 * L); s = Score(bpm, 8, loop=False, tail=6, sd=70 + ord(v[0]), bpb=L, transpose=TR[v]); P = [(c, i * L, L) for i, c in enumerate(H)]; m = hoch(M, -12); lo = 24 if v == 'tideshell' else 36
    s.line('horn', 0, m, .92, layers=3, g=1.2); s.line('trumpet', 0, M if max(a for a, *_ in M) + TR[v] <= 79 else m, .82, layers=3, det=4, g=.9); s.line('trombone', 0, m, .8, layers=2, g=.7); s.line('violins', 0, hoch(M, 12) if max(a for a, *_ in M) <= 72 else M, .85, layers=3); pad(s, P, ['trombone', 'violas', 'violas'], 57, .6, g=.6); low(s, P, .8, (('basses', lo, 2), ('tuba', 28 if lo == 24 else 34, 1)))
    if v != 'dunefang': rotte(s, 0, m, 1., 16, (-12, 0, -12), 1.5, .3, 1. if v == 'tideshell' else .94, .16); pad(s, P, ['choir'] * 3, 62, .5, 3, 'a', g=.5)
    for k in range(8):
        b = k * L
        if v == 'dunefang': hit(s, 'mallet', b, [(0, 1), (o_, .85), (3, .95)], .95, .75, 1.1); hit(s, 'hand', b, J2, .85, .9); hit(s, 'tom', b, [(.75, .6), (2.25, .7), (3.5, .8)], .8, .8); arp(s, P[k:k + 1], 'strum', [0, None, 2, 3, None, 2, 4, None], .5, 50, .8, g=1.)
        if v == 'bronzehorn': hit(s, 'mallet', b, [(0, 1), (2, .85), (3.5, .7)], 1., .68, 1.1); hit(s, 'hand', b, GAL, .7, .85, .8); nep(s, (74, 69)[k % 2], b, .45, k)
        if v == 'tideshell': hit(s, 'mallet', b, [(0, 1), (3, .85), (5, .6)], .95, .72, 1.1); fr(s, b, [(j, 1 if j % 3 == 0 else .5) for j in range(6)], .65); ruf(s, b + 3, HAU, .3, 6, (.8, .95), .45, saat=k); arp(s, P[k:k + 1], 'strum', [0, 2, 3, 4, 3, 2], 1, 45, .8, g=1.)
    if v == 'dunefang': meute(s, 0, 69, 3., .6, 4); meute(s, 28, 74, 3.6, .8, 4); ruf(s, 14, ['ack_dunefang_2', 'attack_dunefang_4', 'ack_dunefang_4'], .45, 6, (.85, 1.15), 1.3, 'lach', 8)
    if v == 'bronzehorn': kehle(s, 0, 32, OB[0], 38, .6, .5); gong(s, 0, 'gong_mf', .6, .6); gong(s, 28, 'gong_f', .7, .6)
    if v == 'tideshell': see(s, 0, 48, .5); s.line('conch', 42, [(38, 6)], 1., g=1.4, layers=3, det=10)
    for b in (0, 4 * L, 7 * L): cym(s, 'cymbal_crash1', b, .6)
    troll(s, 38, 7 * L, L, -10, 0); return s
NEU = {'dunefang': dune, 'bronzehorn': bronze, 'tideshell': tide}
vm.W.clear(); vm.W.update(NEU); vm.META.update({'dunefang': (132, 32), 'bronzehorn': (84, 32), 'tideshell': (168, 48)}); vm.BPB.update({'dunefang': 4, 'bronzehorn': 4, 'tideshell': 6})
_ex = vm.extra
def beide(show=False): _ex(show); extra3()
vm.extra = beide; vm.intro = intro3; vm.sieg = sieg3
if __name__ == '__main__':
    if 'proben' in sys.argv: beide()
    else: vm.lauf()
